import * as echarts from '../../ec-canvas/echarts';

var chart = null; 

function initChart(canvas, width, height, dpr) {
  chart = echarts.init(canvas, null, {
    width: width,
    height: height,
    devicePixelRatio: dpr
  });
  canvas.setChart(chart);

  var option = {

    color: ['#FF6E76', '#58D9F9', '#7CFFB2'],
    legend: {
      data: ['温度', '湿度', '距离'],
      top: 0,
      left: 'center',
      z: 100
    },
    grid: {
      left: '3%', right: '4%', bottom: '3%', top: '15%',
      containLabel: true
    },
    tooltip: {
      trigger: 'axis',
      show: true,
      confine: temperature
    },
    
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: [] 
    },
    
    yAxis: {
      type: 'value',
      splitLine: { lineStyle: { type: 'dashed' } }
    },
    
    series: [
      { name: '温度', type: 'line', smooth: true, data: [] },
      { name: '湿度', type: 'line', smooth: true, data: [] },
      { name: '距离', type: 'line', smooth: true, data: [] }
    ]
  };

  chart.setOption(option);
  return chart;
}

Page({
  data: {

    temp: "--", 
    hum: "--", 
    dist: "--", 
    time: "等待连接...",

    ec: { onInit: initChart },
    
    timer: null 
  },

  onLoad: function () {

    this.refreshAll();

    var that = this;
    this.data.timer = setInterval(function () {
      that.refreshAll();
    }, 2000);
  },

  onUnload: function () {

    if (this.data.timer) {
      clearInterval(this.data.timer);
    }
  },

  refreshAll: function() {
    this.getCurrentData();
    this.getHistoryData();
  },

  getCurrentData: function() {
    var that = this;
    wx.request({
      url: 'http://YOUR_SERVER_IP:8000/getdata/',
      method: 'GET',
      success: function (res) {
        if (res.data.code === 200) {
          that.setData({
            temp: res.data.data.temperature,
            hum: res.data.data.humidity,
            dist: res.data.data.distance,
            time: res.data.data.time
          })
        }
      },
      fail: function(err) {
        console.log("实时数据获取失败", err);
      }
    })
  },

  getHistoryData: function() {
    if (!chart) return;

    wx.request({
      url: 'http://YOUR_SERVER_IP:8000/get_history/',
      method: 'GET',
      success: function (res) {
        if (res.data.code === 200) {
          var d = res.data.data;

          chart.setOption({
            xAxis: {
              data: d.categories
            },
            series: [
              { data: d.temp },
              { data: d.hum },  
              { data: d.dist }  
            ]
          });
        }
      },
      fail: function(err) {
        console.log("历史数据获取失败", err);
      }
    })
  }
})